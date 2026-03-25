#!/usr/bin/env node
/**
 * 知识蒸馏工具 - 从原始内容提取结构化三元组
 * 基于 Graph-Memory 理念实现
 */

import { readFileSync, writeFileSync, existsSync } from 'fs';
import { createHash } from 'crypto';

// 实体类型定义
const ENTITY_TYPES = {
  TASK: { code: 'T', label: '任务', patterns: ['完成', '需要', '待办', '计划', '目标'] },
  SKILL: { code: 'S', label: '技能', patterns: ['掌握', '学会', '能', '会', '技能', '能力'] },
  EVENT: { code: 'E', label: '事件', patterns: ['发生', '进行', '结束', '开始', '完成', '发布'] },
  ENTITY: { code: 'N', label: '实体', patterns: ['使用', '采用', '基于'] },
  CONCEPT: { code: 'C', label: '概念', patterns: ['是', '为', '方法', '理论', '原则', '框架'] },
  DECISION: { code: 'D', label: '决策', patterns: ['决定', '选择', '采用', '放弃', '确定'] }
};

// 关系类型定义
const RELATION_TYPES = {
  HAS: { code: 'has', label: '拥有', patterns: ['有', '拥有', '具备'] },
  IS_A: { code: 'is_a', label: '是', patterns: ['是', '为'] },
  NEEDS: { code: 'needs', label: '需要', patterns: ['需要', '依赖', '要求'] },
  USES: { code: 'uses', label: '使用', patterns: ['使用', '采用', '基于'] },
  LEADS_TO: { code: 'leads_to', label: '导致', patterns: ['导致', '引起', '带来', '使'] },
  PART_OF: { code: 'part_of', label: '部分', patterns: ['属于', '是...的一部分', '包含'] },
  DEPENDS_ON: { code: 'depends_on', label: '依赖', patterns: ['依赖', '基于', '取决于'] },
  RELATED_TO: { code: 'related_to', label: '相关', patterns: ['相关', '有关', '涉及'] }
};

/**
 * 生成唯一ID
 */
function generateId(prefix = 'fact') {
  const hash = createHash('md5').update(Date.now() + Math.random().toString()).digest('hex').substring(0, 8);
  return `${prefix}-${hash}`;
}

/**
 * 推断实体类型
 */
function inferEntityType(text) {
  const lowerText = text.toLowerCase();
  
  for (const [type, config] of Object.entries(ENTITY_TYPES)) {
    for (const pattern of config.patterns) {
      if (lowerText.includes(pattern)) {
        return type;
      }
    }
  }
  
  return 'CONCEPT'; // 默认
}

/**
 * 提取三元组 - 核心函数
 */
function extractTriple(text, context = {}) {
  const results = [];
  
  // 模式 1: "A是B" -> (A, is_a, B)
  const isAPattern = /^(.*?)(?:是|为)(.*)/;
  const isAMatch = text.match(isAPattern);
  if (isAMatch) {
    const subject = isAMatch[1].trim();
    const object = isAMatch[2].trim();
    
    results.push({
      subject: {
        type: inferEntityType(subject),
        name: subject
      },
      predicate: {
        type: 'is_a',
        confidence: 0.9
      },
      object: {
        type: 'VALUE',
        name: object,
        value: object
      },
      source: text
    });
  }
  
  // 模式 2: "A需要B" -> (A, needs, B)
  const needsPattern = /^(.*?)(?:需要|依赖)(.*)/;
  const needsMatch = text.match(needsPattern);
  if (needsMatch && !isAMatch) {
    results.push({
      subject: {
        type: 'TASK',
        name: needsMatch[1].trim()
      },
      predicate: {
        type: 'needs',
        confidence: 0.85
      },
      object: {
        type: 'ENTITY',
        name: needsMatch[2].trim(),
        value: needsMatch[2].trim()
      },
      source: text
    });
  }
  
  // 模式 3: "A使用/采用B" -> (A, uses, B)
  const usesPattern = /^(.*?)(?:使用|采用|基于)(.*)/;
  const usesMatch = text.match(usesPattern);
  if (usesMatch && !isAMatch && !needsMatch) {
    results.push({
      subject: {
        type: inferEntityType(usesMatch[1].trim()),
        name: usesMatch[1].trim()
      },
      predicate: {
        type: 'uses',
        confidence: 0.85
      },
      object: {
        type: 'ENTITY',
        name: usesMatch[2].trim(),
        value: usesMatch[2].trim()
      },
      source: text
    });
  }
  
  // 模式 4: "A决定/选择B" -> (DECISION, made_by, A) + (DECISION, leads_to, B)
  const decisionPattern = /^(.*?)(?:决定|选择|采用)(.*)/;
  const decisionMatch = text.match(decisionPattern);
  if (decisionMatch) {
    const decisionName = `${decisionMatch[1].trim()}${decisionMatch[2].trim()}`;
    
    results.push({
      subject: {
        type: 'DECISION',
        name: decisionName
      },
      predicate: {
        type: 'made_by',
        confidence: 0.9
      },
      object: {
        type: 'ENTITY',
        name: decisionMatch[1].trim(),
        value: decisionMatch[1].trim()
      },
      source: text
    });
  }
  
  // 兜底：如果都没匹配到，生成一个通用FACT
  if (results.length === 0) {
    results.push({
      subject: {
        type: 'FACT',
        name: text.substring(0, 30) + (text.length > 30 ? '...' : '')
      },
      predicate: {
        type: 'related_to',
        confidence: 0.6
      },
      object: {
        type: 'VALUE',
        name: text,
        value: text
      },
      source: text
    });
  }
  
  return results;
}

/**
 * 创建完整的 Fact 对象
 */
function createFact(triple, options = {}) {
  const now = new Date().toISOString();
  const originalTokens = triple.source.length;
  const distilledTokens = Math.ceil(originalTokens * 0.5);
  
  return {
    id: generateId(),
    triple: {
      subject: triple.subject,
      predicate: triple.predicate,
      object: triple.object
    },
    content: {
      statement: triple.source,
      context: options.context || '',
      source: {
        type: options.sourceType || 'conversation',
        reference: options.reference || ''
      }
    },
    metadata: {
      created_at: now,
      updated_at: now,
      session_id: options.sessionId || '',
      access_count: 0,
      last_accessed: null
    },
    lifecycle: {
      status: 'active',
      superseded_by: null,
      valid_from: now.split('T')[0],
      valid_until: null,
      ttl_days: 365
    },
    distillation: {
      original_tokens: originalTokens,
      distilled_tokens: distilledTokens,
      compression_ratio: (originalTokens - distilledTokens) / originalTokens,
      extracted_from: options.extractedFrom || [],
      merge_count: 0
    },
    tags: options.tags || ['auto-extracted'],
    priority: options.priority || 1
  };
}

/**
 * 计算 Jaccard 相似度
 */
function jaccardSimilarity(text1, text2) {
  const set1 = new Set(text1.toLowerCase().split(''));
  const set2 = new Set(text2.toLowerCase().split(''));
  const intersection = new Set([...set1].filter(x => set2.has(x)));
  const union = new Set([...set1, ...set2]);
  return intersection.size / union.size;
}

/**
 * 去重检测
 */
function findDuplicates(newFact, existingFacts, threshold = 0.85) {
  const duplicates = [];
  
  for (const existing of existingFacts) {
    const sim = jaccardSimilarity(
      newFact.content.statement,
      existing.content.statement
    );
    
    if (sim >= threshold) {
      duplicates.push({ fact: existing, similarity: sim });
    }
  }
  
  return duplicates.sort((a, b) => b.similarity - a.similarity);
}

/**
 * 主函数：从文本提取事实
 */
export function distillFromText(text, options = {}) {
  console.log(`🧠 知识蒸馏: "${text.substring(0, 50)}${text.length > 50 ? '...' : ''}"`);
  
  // 分割成句子（简化版）
  const sentences = text.split(/[。！？\n]/).filter(s => s.trim().length > 5);
  
  const facts = [];
  for (const sentence of sentences) {
    const triples = extractTriple(sentence.trim(), options);
    for (const triple of triples) {
      const fact = createFact(triple, options);
      facts.push(fact);
      console.log(`   ✓ 提取: [${fact.triple.subject.type}] ${fact.triple.subject.name} --${fact.triple.predicate.type}--> ${fact.triple.object.name}`);
    }
  }
  
  console.log(`📊 共提取 ${facts.length} 个事实，平均压缩比 ${(facts.reduce((a, f) => a + f.distillation.compression_ratio, 0) / facts.length * 100).toFixed(0)}%`);
  
  return facts;
}

/**
 * 合并到现有知识库
 */
export function mergeToKnowledgeBase(newFacts, existingItemsPath) {
  let existing = { items: [], entity_index: {} };
  
  if (existsSync(existingItemsPath)) {
    existing = JSON.parse(readFileSync(existingItemsPath, 'utf-8'));
  }
  
  const merged = [...existing.items];
  let added = 0;
  let merged_count = 0;
  let superseded = 0;
  
  for (const newFact of newFacts) {
    const duplicates = findDuplicates(newFact, merged);
    
    if (duplicates.length === 0) {
      // 无重复，直接添加
      merged.push(newFact);
      added++;
    } else if (duplicates[0].similarity >= 0.95) {
      // 高度相似，更新现有
      const existingFact = duplicates[0].fact;
      existingFact.content.statement = newFact.content.statement;
      existingFact.metadata.updated_at = new Date().toISOString();
      existingFact.distillation.merge_count++;
      merged_count++;
    } else {
      // 中度相似，标记 superseded
      const existingFact = duplicates[0].fact;
      existingFact.lifecycle.status = 'superseded';
      existingFact.lifecycle.superseded_by = newFact.id;
      merged.push(newFact);
      superseded++;
    }
  }
  
  // 更新统计
  const result = {
    schema_version: '3.0',
    schema_name: 'graph-memory-triple',
    last_distilled: new Date().toISOString(),
    distillation_stats: {
      total_facts: merged.length,
      active_facts: merged.filter(i => i.lifecycle.status === 'active').length,
      superseded_facts: merged.filter(i => i.lifecycle.status === 'superseded').length,
      compression_ratio: merged.reduce((a, f) => a + f.distillation.compression_ratio, 0) / merged.length
    },
    items: merged,
    entity_index: buildEntityIndex(merged),
    relation_graph: buildRelationGraph(merged)
  };
  
  writeFileSync(existingItemsPath, JSON.stringify(result, null, 2));
  
  console.log(`\n✅ 合并完成:`);
  console.log(`   - 新增: ${added}`);
  console.log(`   - 更新: ${merged_count}`);
  console.log(`   - 替代: ${superseded}`);
  console.log(`   - 总计: ${merged.length}`);
  
  return result;
}

/**
 * 构建实体索引
 */
function buildEntityIndex(items) {
  const index = {};
  
  for (const item of items) {
    const { subject, object } = item.triple;
    const subjKey = `${subject.type}:${subject.name}`;
    
    if (!index[subjKey]) index[subjKey] = [];
    if (!index[subjKey].includes(item.id)) {
      index[subjKey].push(item.id);
    }
    
    if (object.type !== 'VALUE') {
      const objKey = `${object.type}:${object.name}`;
      if (!index[objKey]) index[objKey] = [];
      if (!index[objKey].includes(item.id)) {
        index[objKey].push(item.id);
      }
    }
  }
  
  return index;
}

/**
 * 构建关系图
 */
function buildRelationGraph(items) {
  return {
    nodes: items.map(i => ({
      id: i.id,
      type: i.triple.subject.type,
      name: i.triple.subject.name
    })),
    edges: items.map(i => ({
      source: i.id,
      predicate: i.triple.predicate.type,
      target: i.triple.object.type === 'VALUE' ? i.triple.object.value : i.triple.object.name
    }))
  };
}

// CLI 支持
if (process.argv[1].endsWith('distill.mjs')) {
  const text = process.argv[2];
  const outputPath = process.argv[3];
  
  if (!text) {
    console.log('Usage: node distill.mjs "要蒸馏的文本" [输出文件路径]');
    console.log('\nExample:');
    console.log('  node distill.mjs "孙总决定采用本地部署方案" memory/areas/topics/test/items.json');
    process.exit(0);
  }
  
  const facts = distillFromText(text, {
    context: 'CLI提取',
    sourceType: 'cli',
    tags: ['manual']
  });
  
  if (outputPath) {
    mergeToKnowledgeBase(facts, outputPath);
  } else {
    console.log('\n提取结果:');
    console.log(JSON.stringify(facts, null, 2));
  }
}

export default { distillFromText, mergeToKnowledgeBase, extractTriple };
